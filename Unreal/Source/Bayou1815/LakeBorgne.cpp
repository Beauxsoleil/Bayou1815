#include "LakeBorgne.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"

// Relative metres. The intermediate capture times and approach lanes are illustrative.
const ALakeBorgne::Vessel ALakeBorgne::Line[]={
    {23,0,-58,130},{5,0,-29,115},{156,22,0,100},{163,22,29,109},{162,0,58,122}
};
const double ALakeBorgne::Marks[]={0,20,79,100,130};
namespace {
double Ease(double X) { X=FMath::Clamp(X,0.,1.);return X*X*(3-2*X); }
double Lift(int I,double M) {return 4.2*sin(M*1.37+I*3.71);}
double Train(double M) {return -147*Ease((M-100)/4);}
// Keep the boarding space amidships clear and the aft watch outside the hatch.
struct Watchman {double X,Y,Heading,Scale; int Body,Face;};
constexpr Watchman Watch[]={
    {-392,-121,18,.99,8,3},{-304,125,-17,1.04,13,0},
    {-203,-129,9,.96,12,2},{-123,134,-8,1.,8,1},
    {113,136,-24,1.01,12,3},{202,88,19,.98,11,1},
    {340,-115,35,1.035,11,2},{453,113,-18,.956,8,0}
};
struct LaunchRoute {
    int Target,Row;
    double Lane,Arrival;
    bool Lead;
    explicit LaunchRoute(int I) {
        Lead=I<7;
        Target=Lead?2:(I-7)%5;
        Row=Lead?(I<3?0:1):(I-7)/5;
        Lane=Lead?(I<3?I-1:I-4.5):((Row+1)%3-1);
        Arrival=Lead?(I<3?79.:88.):ALakeBorgne::Line[Target].End-4+Row*.66;
    }
    double Progress(double M) const {
        double T=FMath::Clamp((M-(Lead?0:10))/(Arrival-(Lead?0:10)),0.,1.);
        return Lead?T:(Target==2?T*T*T:T);
    }
    FVector Position(int I,double M) const {
        const auto& Ship=ALakeBorgne::Line[Target];
        double U=Progress(M),Back=Lead?Ease((M-Arrival)/6):0;
        double X=Lead?109+Row*17:146+(Row/3)*17+Target*2.6+(Target==2?14:0);
        X+=1.27*sin(2.14*I);
        double Stop=Ship.X+(Lead?13:Target==2?25:13.2)+(Lead?0:(Row/3)*12);
        double Y=Ship.Y+Lane*(Lead?8.25:8.8)+.41*sin(I+U*3);
        double Z=.051*sin(1.92*M+I);
        if(Lead) {
            if(I<2) Z-=4.1*Back;
            else if(I==2) Y+=7.1*Back;
            else if(I==3 || I==6) Y+=(I==3?-1.4:-2.8)*Back;
        }
        return FVector(FMath::Lerp(X,Stop,U),Y,Z)*100;
    }
};
}
ALakeBorgne::ALakeBorgne() {
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Squadron")));
}
void ALakeBorgne::BeginPlay() {
    Super::BeginPlay();
    const TCHAR* Names[]={TEXT("USDeck"),TEXT("Swivel"),TEXT("Launch"),TEXT("Sweep"),TEXT("Oarsman0"),
        TEXT("Oarsman1"),TEXT("Thwarts0"),TEXT("Thwarts1"),TEXT("Deckhand"),TEXT("Boarder"),TEXT("Ensign"),
        TEXT("Gunner"),TEXT("Lookout"),TEXT("Mate"),TEXT("Portrait0"),TEXT("Portrait1"),TEXT("Portrait2"),
        TEXT("Portrait3"),TEXT("Shirt0"),TEXT("Shirt1"),TEXT("Forearm"),TEXT("DeckTrim"),TEXT("CarriageTrim")};
    static_assert(UE_ARRAY_COUNT(Names)==UE_ARRAY_COUNT(Parts));
    for(auto Name:Names) {
        auto* C=NewObject<UInstancedStaticMeshComponent>(this);
        C->SetupAttachment(RootComponent);
        C->SetMobility(EComponentMobility::Movable);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Bayou/Models/%s.%s"),Name,Name)));
        C->RegisterComponent();
        Models.Add(C);
    }
    auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Bayou/M_Powder.M_Powder"));
    auto* Plane=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Plane.Plane"));
    auto* Wake=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Bayou/M_LaunchWake.M_LaunchWake"));
    for(int i=0;i<42;i++) {
        auto* C=NewObject<UStaticMeshComponent>(this);
        C->SetupAttachment(RootComponent);
        C->SetMobility(EComponentMobility::Movable);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetStaticMesh(Plane);
        C->SetCastShadow(false);
        C->RegisterComponent();
        C->SetWorldScale3D(FVector(20,13,1));
        Wakes.Add(C);
        Foam.Add(C->CreateDynamicMaterialInstance(0,Wake));
    }
    for(int i=0;i<27;i++) {
        auto* C=NewObject<UStaticMeshComponent>(this);
        C->SetupAttachment(RootComponent);
        C->SetMobility(EComponentMobility::Movable);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetStaticMesh(Plane);
        C->SetCastShadow(false);
        C->RegisterComponent();
        auto* M=C->CreateDynamicMaterialInstance(0,Material);
        M->SetScalarParameterValue(TEXT("Seed"),.761*i);
        Clouds.Add(C); Smoke.Add(M);
    }
    Report=LoadObject<USoundWave>(nullptr,TEXT("/Game/Bayou/Report.Report"));
    Volley=LoadObject<USoundWave>(nullptr,TEXT("/Game/Bayou/Volley.Volley"));
    FormFleet();
    UE_LOG(LogTemp,Display,TEXT("BAYOU_LAKE gunboats %d launches %d sweeps %d"),Parts[0].Num(),Parts[2].Num(),Parts[3].Num());
}
void ALakeBorgne::Chapter(int D) {
    double T=D>0?130:0;
    for(double Mark:Marks) {
        if(D>0 && Mark>Minute+.01) T=FMath::Min(T,Mark);
        if(D<0 && Mark<Minute-.1) T=FMath::Max(T,Mark);
    }
    Minute=T;
    Paused=true;
}
FString ALakeBorgne::Phase() const {
    if(Minute>=130) return TEXT("No. 23 surrenders");
    if(Minute>=100) return TEXT("The flagship falls");
    if(Minute>=79) return TEXT("Boarders reach No. 156");
    if(Minute>=20) return TEXT("Both sides exchange fire");
    if(Minute>=12) return TEXT("The gunboats open fire");
    return TEXT("The British advance");
}
FVector ALakeBorgne::DeckStation() {
    constexpr int Order[]={2,3,4,1,0};
    ViewIndex=(ViewIndex+1)%5;
    Station=Order[ViewIndex];
    const auto& Ship=Line[Station];
    FVector P(Ship.X*100+57,Ship.Y*100-75,0);
    P.Z=Deck(P);
    return P;
}
double ALakeBorgne::Deck(FVector P) const {
    for(int i=0;i<5;i++) {
        double X=P.X-Line[i].X*100,Y=P.Y-Line[i].Y*100;
        if(FMath::Abs(X)<681 && FMath::Abs(Y)<166-.00022*X*X) {
            bool Hatch=FMath::Abs(X+320)<124 && FMath::Abs(Y)<78;
            return (Hatch?132:114)+Lift(i,Minute);
        }
    }
    return -250;
}
bool ALakeBorgne::Obstacle(FVector P) const {
    for(auto& S:Line) {
        double X=P.X-S.X*100,Y=P.Y-S.Y*100;
        if(FMath::Abs(X)>850 || FMath::Abs(Y)>250) continue;
        for(auto& W:Watch) if(FMath::Square(X-W.X)+FMath::Square(Y-W.Y)<44*44) return true;
        if(X<-444 && X>-604 && FMath::Abs(FMath::Abs(Y)-61)<47) return true;
        if(FMath::Abs(Y)<63 && FMath::Abs(X+75)<55) return true;
        if(FMath::Abs(Y)<79 && X>242 && X<670) return true;
    }
    return false;
}
bool ALakeBorgne::Hull(FVector P) const {
    for(auto& S:Line) {
        double X=P.X-S.X*100,Y=P.Y-S.Y*100;
        if(FMath::Abs(X)<906 && FMath::Abs(Y)<278-.00022*X*X) return true;
    }
    return false;
}
void ALakeBorgne::FormFleet() {
    for(auto& Batch:Parts) Batch.Reset();
    for(int i=0;i<5;i++) {
        auto& S=Line[i];
        FVector P(S.X*100,S.Y*100,Lift(i,Minute));
        Parts[0].Emplace(FRotator(0,180,0),P);
        double Time=Minute-12-i*1.4;
        double Age=Time-9*floor(Time/9);
        double Shot=Minute-Age;
        bool Firing=Time>=0 && (Shot<S.End || (i==2 && Shot>=104 && Shot<125));
        double Kick=Firing?Ease(Age/.115)*(1.-Ease((Age-.21)/3.1)):0;
        double Traverse=i==2?Train(Minute):0;
        FVector Bearing=FRotator(0,Traverse,0).Vector();
        Parts[1].Emplace(FRotator(0,180+Traverse,0),P+FVector(430,0,115)-Bearing*(42*Kick));
        Parts[21].Emplace(FRotator::ZeroRotator,P);
        Parts[22].Emplace(FRotator(0,Traverse,0),P+FVector(430,0,115)-Bearing*(42*Kick));
        double Strike=Ease((Minute-S.End+2.6)/2.6);
        Parts[10].Emplace(FRotator(0,6*sin(3.8*Minute+i),0),P+FVector(-825+35*Strike,0,510-245*Strike),FVector(1.-.998*Strike));
        for(int k=0;k<UE_ARRAY_COUNT(Watch);k++) {
            const auto& W=Watch[k];
            double Phase=Minute*1.34+5.7*k+3.3*i;
            double Duck=Firing?Ease(Age/.13)*(1.-Ease((Age-.15)/.94)):0;
            FRotator Stance(0,W.Heading,0);
            FTransform Body(Stance,P+FVector(W.X,W.Y,114+W.Scale*90),FVector(W.Scale));
            Parts[W.Body].Add(Body);
            FRotator Gaze(-3+4*sin(.78*Phase)-13*Duck,16*sin(Phase*.54)+6*cos(Phase),3*sin(Phase*.73));
            Parts[14+W.Face].Add(FTransform(Gaze,FVector(4,0,54))*Body);
        }
        for(int k=0;k<3;k++) {
            double T=Ease((Minute-S.End+5-k*.48)/4.);
            FVector A(882+k*41,(k-1)*51,-340),B(95+k*74,(k-1)*64,204);
            Parts[9].Emplace(FRotator(0,171+k*9,0),P+FMath::Lerp(A,B,T)+FVector(0,0,450*FMath::Min(1.,T*8)*(1-T)+46*sin(T*PI)));
        }
    }
    for(int i=0;i<42;i++) {
        const LaunchRoute Route(i);
        const double T=Minute*120/130,U=Route.Progress(Minute);
        const double Stroke=3.84*T+i*.59,Force=1.-Ease((U-.88)/.12);
        const double Roll=2.31*sin(T*2+i)+(i<2?68*Ease((Minute-79)/5):0);
        FTransform Boat(FRotator(.51*sin(T*2.4+i),2.4*sin(i+4*U),Roll),Route.Position(i,Minute));
        Parts[2].Add(Boat);
        FVector HullPos=Boat.GetLocation();
        Wakes[i]->SetVisibility(Force>0 && HullPos.Z>-22);
        Wakes[i]->SetWorldLocation(FVector(HullPos.X+469,HullPos.Y,3.5));
        Foam[i]->SetVectorParameterValue(TEXT("Boat"),FLinearColor(HullPos.X*.01,HullPos.Y*.01,Boat.GetRotation().GetForwardVector().Y,1));
        Foam[i]->SetScalarParameterValue(TEXT("Energy"),Force*(Route.Lead?1.:Ease((Minute-10)/3)));

        for(int j=0;j<5;j++) for(int Side:{-1,1}) {
            int Style=((i*37+j*13+(Side>0?8:0))%11)<5;
            double Build=1+.028*sin(i*23+j*31+Side*4);
            const double X=-200+j*99,S=sin(Stroke+.035*j)*Force;
            FVector Seat(X,Side*68,0);
            Parts[6+Style].Add(FTransform(Seat)*Boat);
            FTransform Torso(FRotator(4-12*S,2*sin(i+j),0),Seat+FVector(0,0,50),FVector(Build));
            Parts[4+Style].Add(Torso*Boat);
            const double Yaw=(Side>0?0:180)+Side*29*S;
            const double Dip=12-10.7*cos(Stroke+.035*j)*Force-5*(1-Force);
            FTransform Oar(FRotator(0,Yaw,Dip),FVector(X+34,Side*115,76));
            Parts[3].Add(Oar*Boat);
            // Work in the boat frame, before pitch and roll. Each hand targets
            // its own point on the rigid handle. Solve the elbow in a plane
            // biased outwards so the wrists never cross between strokes.
            for(int Arm:{-1,1}) {
                FVector Shoulder=Torso.TransformPosition(FVector(2,Arm*17.5,42));
                double Grip=Arm==Side?-35.5:-56.7;
                FVector Wrist=Oar.TransformPosition(FVector(0,Grip,1.6));
                FVector Delta=Wrist-Shoulder;
                double Reach=Delta.Size();
                FVector Axis=Delta.GetSafeNormal();
                FVector Bias=FVector::VectorPlaneProject(FVector(-.33,Arm*.63,-1),Axis).GetSafeNormal();
                double Bend=sqrt(FMath::Max(0.,31.*31.-Reach*Reach*.25));
                FVector Elbow=Shoulder+Delta*.5+Bias*Bend;
                auto Segment=[](FVector Start,FVector End) {
                    FVector D=End-Start;
                    return FTransform(FQuat::FindBetweenNormals(FVector::DownVector,D.GetSafeNormal()),Start,FVector(1,1,D.Size()/31.));
                };
                FTransform Lower=Segment(Elbow,Wrist);
                Parts[18+Style].Add(Segment(Shoulder,Elbow)*Boat);
                Parts[20].Add(Lower*Boat);
#if !UE_BUILD_SHIPPING
                MaxGripError=FMath::Max(MaxGripError,FVector::Dist((Lower*Boat).TransformPosition(FVector(0,0,-31)),Boat.TransformPosition(Wrist)));
#endif
            }
        }
        Parts[9].Add(FTransform(FRotator(0,175+4*sin(i),0),FVector(337,0,142))*Boat);
    }
    for(int i=0;i<Models.Num();i++) {
        auto* C=Models[i].Get();
        if(!C->GetInstanceCount()) C->AddInstances(Parts[i],false,false,false);
        else C->BatchUpdateInstancesTransforms(0,Parts[i],false,true,true);
    }
    Previous=Minute;
}
void ALakeBorgne::Advance(float Dt,FVector Eye) {
    const double Old=Minute;
    if(!Paused) Minute=FMath::Min(130.,Minute+Dt*130./120.);
    if(Minute>=130) Paused=true;
    if(Minute!=Previous) FormFleet();
    // Reconstruct smoke from the shot time so a seek never depends on prior frames.
    for(int i=0;i<Clouds.Num();i++) {
        const bool US=i<20;
        int G=US?i/4:(i-20)*6,K=US?i%4:0;
        double Start=US?12+G*1.4+K*.13:20+G*.21;
        double Period=US?9:12;
        double Shot=Start+floor((Minute-Start)/Period)*Period;
        double Age=(Minute-Shot)/(US?6.:4.8);
        bool Visible=Shot>=Start && Age<1.;
        FVector P;
        if(US) {
            const auto& Ship=Line[G];
            Visible &= Shot<Ship.End || (G==2 && Shot>=104 && Shot<125);
            double A=G==2?Train(Shot)*PI/180:0;
            P=FVector(Ship.X+4.3,Ship.Y,1.96)+FVector(cos(A),sin(A),0)*(2.81+Age*4.2);
        } else {
            const LaunchRoute R(G);
            Visible &= Shot<R.Arrival-2;
            P=R.Position(G,Shot)*.01+FVector(-4.72-3*Age,0,1.04);
        }
        auto* C=Clouds[i].Get();
        C->SetVisibility(Visible);
        if(!Visible) continue;
        P+=FVector(.32*K*Age,(3.8+sin(i*8)*2.3)*Age,(4.2+K*.66)*Age);
        P*=100;
        if(K==0 && Old<Shot && Shot<=Minute) {
            auto* Sound=US?Report.Get():Volley.Get();
            if(Sound) UGameplayStatics::PlaySoundAtLocation(this,Sound,P,.54/(1+FVector::Dist(P,Eye)*.00034),.92+.063*sin(i+Shot));
        }
        auto Aim=FRotationMatrix::MakeFromZX((Eye-P).GetSafeNormal(),FVector::RightVector).ToQuat();
        C->SetWorldLocationAndRotation(P,Aim);
        double Size=(US?1.82:1.23)+Age*(US?10:6);
        C->SetWorldScale3D(FVector(Size*1.23,Size,1));
        Smoke[i]->SetScalarParameterValue(TEXT("Age"),Age);
    }
}
